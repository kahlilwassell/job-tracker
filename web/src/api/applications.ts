import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api, type ApplicationCreate } from './client'

const applicationsKey = ['applications'] as const

export function useApplications() {
  return useQuery({
    queryKey: applicationsKey,
    queryFn: async () => {
      const { data, error } = await api.GET('/applications')
      if (error) throw new Error('Could not load applications')
      return data
    },
  })
}

export function useCreateApplication() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: async (body: ApplicationCreate) => {
      const { data, error } = await api.POST('/applications', { body })
      if (error) throw new Error('Could not save the application')
      return data
    },
    onSuccess: () => queryClient.invalidateQueries({ queryKey: applicationsKey }),
  })
}
